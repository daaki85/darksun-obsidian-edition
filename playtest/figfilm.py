"""figfilm.py: film the foes of a test fight and prove, pixel by pixel, which of their pictures the game drew.
  python3 figfilm.py record DIR [SECONDS]          a fight that is on, filmed into DIR (v.raw, log.jsonl)
  python3 figfilm.py --rav record DIR [SECONDS]    the same in Wake of the Ravager ($WORK/rav.pid)
  python3 figfilm.py [--rav] --fallen record DIR   the hit and the fallen picture (24, 25) of each foe, asked for by hand:
                                                   neither game shows them by itself. The party guards throughout
  python3 figfilm.py --every record DIR 28         every walk, strike and fall of an Isles figure in Shattered Lands, asked
                                                   for by hand: start it in the party's turn, as nobody acts. The first
                                                   foe of each name plays; all 26 pictures are on film in 27 seconds
  python3 figfilm.py [--rav] check DIR FOE=ART ... each foe's frames against art/grey-isles' ART: which of the 26
                                                   (0-14 the walking bank, 15-25 the combat bank) were on screen,
                                                   and the share of exact pixels at the best grab. ART a number: that
                                                   picture in the Loader's copy of the game's objects file (8602)

While it records, the party's hit points are put to 150 four times a second and the foes' to 90, with no PSP, so nobody
dies and a psionic foe (the floater) comes in to fight. The party guards (G) for the first third. After that the game's
Computer Control plays members 1 to 3 and the foes have 1 HP: each dies at its next wound. Memory edits: quick saves and
autosaves off, never save after. The window at 0, 0 (loadsave.sh does it for Shattered Lands; ravload.sh doesn't), the
combat log hidden (panel.sh hide). A name on two foes counts as one, so give each its own.

How (logs/2026-12-22-figures-on-film.md): a map thing's record holds the drawn frame's top left on the map (+3, +5), its
number, width and height (+11h, +12h, +13h; the sequel's +12h to +14h), its bank (+0: 15h and 1Dh while the combat bank
plays) and its next animation step (+17h; +18h). The window shows it 2 to 5 grabs later at 60 a second."""
import argparse, collections, json, os, struct, subprocess, sys, time
import numpy as np
PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from paths import WORK  # noqa: E402
from dsloader import game, ravager  # noqa: E402

Kind = collections.namedtuple('Kind', 'pid things size camera frame turn control creature zoom')
SL = Kind('dsun.pid', 0x6694, 0x20, 0x1178, 0x11, 0x4979, 0x21, game.CREATURE_SIZE, 1)
RAV = Kind('rav.pid', 0x67BB, 0x25, 0x1408, 0x12, 0x426D, 0x18, ravager.CREATURE_SIZE, 2)
HIT, FALLEN = 28, 68  # (the figures' own animation steps, in grey-isles' SCMD)
# (the first step of each stance, walk and swing, by facing: isles.motion's slots; west is the east turned round)
EVERY = (34, 35, 41, 0, 1, 7, 17, 18, 24, 51, 52, 58, 45, 11, HIT, 34, FALLEN)
FPS, W, H, BASE, AFTER, NEAR = 60, 320, 200, 15, range(23), 12  # (NEAR: day and night move a shade by up to 12)


def attach(kind):
    from dsloader.__main__ import connect
    pid = int(open(os.path.join(WORK, kind.pid)).read().split()[0])
    link = lambda: connect(argparse.Namespace(pid=pid, host_base=None))  # noqa: E731
    g = link()
    ds = game.find_data_segment(g)
    if kind is SL:
        return g, ds * 16, game.GameData(g, ds, game.rules_from_settings({}))
    from dsloader import ravlog
    quiet = link()
    quiet.write = lambda *a, **k: None  # (the dice log's reading only)
    log = ravlog.RavDiceLog(quiet)
    log.attach()
    return g, ds * 16, log.game


def ask(g, kind, things, at, name, now, done, every):
    """Six seconds a round: the hit picture for a moment, then the fallen one, written once each. EVERY: a second and
    a half for each of its steps, and the game plays on from there."""
    if every:
        turn = int(now / 1.5) - 1
        step = EVERY[turn] if 0 <= turn < len(EVERY) else None
    else:
        turn = now // 6
        step = HIT if 1 < now % 6 < 2 else FALLEN if 3 < now % 6 < 5.5 else None
    if step is not None and things[0] != 0xFF and done.get(name) != (step, turn):
        done[name] = (step, turn)
        g.write(at + kind.frame + 6, bytes([step]))
        g.write(at, bytes([things[0] & ~0x08 | 0x01]))


def record(kind, out, seconds, fallen=False, every=False):
    g, ds, gd = attach(kind)
    off, seg = struct.unpack('<HH', g.read(ds + (ravager.CREATURES_PTR if kind is RAV else game.CREATURES_PTR), 4))
    os.makedirs(out, exist_ok=True)
    wide, high = W * kind.zoom, 240 * kind.zoom
    rows = np.arange(H) * 12 // 5 if kind is RAV else np.arange(H) * 6 // 5  # (the window's row for each of the game's)
    film = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-f', 'x11grab', '-framerate', str(FPS), '-video_size',
                             f'{wide}x{high}', '-i', os.environ['DISPLAY'] + '+0,0', '-t', str(seconds), '-pix_fmt',
                             'rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    names, done, start, last, pressed, n = {}, {}, time.time(), 0, 0, 0
    with open(os.path.join(out, 'v.raw'), 'wb') as video, open(os.path.join(out, 'log.jsonl'), 'w') as log:
        while len(grab := film.stdout.read(wide * high * 3)) == wide * high * 3:
            camera = struct.unpack('<hh', g.read(ds + kind.camera, 4))
            things = g.read(ds + kind.things, 64 * kind.size)
            video.write(np.frombuffer(grab, np.uint8).reshape(high, wide, 3)[rows][:, ::kind.zoom].tobytes())
            now, late = time.time(), time.time() - start > seconds / 3 and not (fallen or every)
            if now - last > .25:
                last = now
                turn = struct.unpack('<H', g.read(ds + kind.turn, 2))[0]
                for c, creature in gd.combatants().items():
                    at = seg * 16 + off + creature * kind.creature
                    if c < 4:
                        switch = g.read(at + kind.control, 1)[0]
                        g.write(at + kind.control, bytes([switch | 0x20 if late and c else switch & ~0x20]))
                        g.write(at, struct.pack('<H', 150))
                    elif c < 64:
                        names[c] = gd.creature_name(creature)
                        if struct.unpack('<h', g.read(at, 2))[0] > 0:
                            g.write(at, struct.pack('<HH', 1 if late else 90, 0))  # (HP, PSP)
                if (turn == 0 or turn < 4 and not late) and now - pressed > 1 and not every:
                    pressed = now
                    subprocess.Popen(['xdotool', 'key', 'g'])
            if fallen or every:
                for c, name in names.items():
                    at = c * kind.size
                    ask(g, kind, things[at:at + kind.size], ds + kind.things + at, name, now - start, done, every)
            log.write(json.dumps([n, *camera, [(name, things[c * kind.size:][:kind.size].hex())
                                               for c, name in names.items()]]) + '\n')
            n += 1
    print(n, 'grabs of', ', '.join(names.values()))


def palette(kind):
    if kind is RAV:
        from dsloader import ravitems
        raw = ravitems.region_palettes(os.path.join(WORK, 'rav'))[1]
        return np.array([[v * 4 + v // 16 for v in raw[3 * i:3 * i + 3]] for i in range(256)], int)
    from dsloader import art, gff
    chunks = gff.read_gff(open(os.path.join(WORK, 'inst', 'GPLDATA.GFF'), 'rb').read())
    return np.array(art.palette_colours(chunks['PAL ', 1]), int)


def banks(kind, name):
    """The walking and the combat bank: a picture's number in the Loader's copy, or an Isles figure's name."""
    from dsloader import gff, icons, isles
    if not name.isdigit():  # (Wake shows Shattered Lands' in its colours where it has none)
        return [isles.picture(name, part, kind is RAV) for part in ('base', 'combat')]
    copy = ravager.OBJECTS_COPY if kind is RAV else icons.OBJECTS_FILE
    with open(os.path.join(PT, '..', 'obsidian-edition', 'dos', copy), 'rb') as f:
        chunks = gff.read_gff(f.read())
    return [chunks['BMP ', int(name)], chunks['CBMP', int(name)] if kind is RAV else chunks['BMP ', int(name) + 1]]


def pictures(kind, name):
    """The figure's frames as the games draw them (an Isles figure's 26): palette numbers, -1 where nothing is drawn."""
    from dsloader import art
    out = []
    for chunk in banks(kind, name):
        for i in range(struct.unpack_from('<H', chunk, 4)[0]):
            wide, high, rows = art.decode_frame(chunk, i)
            a = np.array([[-1 if v is None else v for v in row] for row in rows], int).reshape(high, wide)
            ys, xs = np.where(a >= 0)
            out.append(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
    return out


def exact(grab, a, x, y, colours):
    """The share of the picture's pixels the grab shows at x, y, facing either way (0 when it is off the view)."""
    best = 0
    for side in (a, a[:, ::-1]):
        ys, xs = np.where(side >= 0)
        if x < 0 or y < 0 or x + a.shape[1] > W or y + a.shape[0] > H:
            return 0
        off = np.abs(grab[ys + y, xs + x].astype(int) - colours[side[ys, xs]]).max(1)
        best = max(best, float((off <= NEAR).mean()))
    return best


def check(kind, folder, foes):
    log = [json.loads(line) for line in open(os.path.join(folder, 'log.jsonl'))]
    video = np.memmap(os.path.join(folder, 'v.raw'), np.uint8, 'r')[:len(log) * W * H * 3].reshape(-1, H, W, 3)
    colours = palette(kind)
    for foe, name in foes:
        frames, seen, was = pictures(kind, name), {}, None
        for n, cx, cy, things in log:
            for who, record_ in things:
                b = bytes.fromhex(record_)
                if who != foe or b[0] == 0xFF:  # (FFh: dead and gone)
                    continue
                x, y = struct.unpack_from('<hh', b, 3)
                number = b[kind.frame] + (BASE if b[0] & 4 else 0)
                now = (number, x - cx, y - cy)
                if now == was or number >= len(frames) or frames[number].shape != (b[kind.frame + 2], b[kind.frame + 1]):
                    continue
                was = now
                for k in AFTER:
                    if seen.get(number, 0) >= .985 or n + k >= len(video):
                        break
                    seen[number] = max(seen.get(number, 0), exact(video[n + k], frames[number], *now[1:], colours))
        print(foe, ' '.join(f'{i}:{seen[i]:.2f}' for i in sorted(seen)), 'not seen',
              [i for i in range(len(frames)) if i not in seen])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--rav', action='store_true')
    parser.add_argument('--fallen', action='store_true')
    parser.add_argument('--every', action='store_true')
    parser.add_argument('command', choices=('record', 'check'))
    parser.add_argument('folder')
    parser.add_argument('rest', nargs='*')
    args = parser.parse_args()
    which = RAV if args.rav else SL
    if args.command == 'record':
        record(which, args.folder, float(args.rest[0]) if args.rest else 66, args.fallen, args.every)
    else:
        check(which, args.folder, [pair.split('=') for pair in args.rest])
