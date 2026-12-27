"""textfilm.py: film a fight on Dark Sun Recompiled's wide view and count, frame by frame, how much of each name over a
figure ("Miss", a spell's name, a charge, the chance to hit) is on the screen.
  python3 textfilm.py [--rav] film OUT.mp4 SECONDS     the window's 1920x1080 picture (loadsave.sh's window made 1930x1113) into
                                                       OUT.mp4, with every text the Loader puts up in OUT.jsonl
  python3 textfilm.py measure OUT.mp4 [CUT]            each text's frames: whole, cut or missing. CUT a folder for its cut frames
A text's own ink is known dot for dot from its slot in the helper's tail (dsloader/labels.py), so its best fit anywhere on the
frame says what share of it is there. A text's first 3 and last 7 frames are not counted (the film begins up to 0.2 s after
its log)."""
import argparse, json, os, struct, subprocess, sys, time

import numpy as np

PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from paths import WORK  # noqa: E402
from dsloader import game, labels  # noqa: E402

FPS, W, H, SCALE = 30, 1920, 1080, 3
WHOLE = .97         # (the share of a text's ink that makes it whole: the film is packed)


def film(rav, out, seconds):
    from dsloader.__main__ import connect
    g = connect(argparse.Namespace(pid=int(open(os.path.join(WORK, 'dsun.pid')).read().split()[0]), host_base=None))
    ds = game.find_data_segment(g) * 16
    header = tsr(g)
    things, size, feet, camera, screen = (0x67BB, 0x25, 0x0A, 0x1408, 0x0DAB) if rav else (0x6694, 0x20, 9, 0x1178, 0x0BC9)
    camera_run = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'x11grab', '-framerate', str(FPS), '-video_size',
                                   f'{W}x{H}', '-i', os.environ['DISPLAY'] + '+5,28', '-t', str(seconds), '-c:v', 'libx264',
                                   '-preset', 'ultrafast', '-crf', '10', '-pix_fmt', 'yuv444p', out])
    began = time.time()
    with open(out.rsplit('.', 1)[0] + '.jsonl', 'w') as log:
        while camera_run.poll() is None:
            at, now = labels.slots_at(g, header), time.time() - began
            view = struct.unpack('<hh', g.read(ds + camera, 4))
            on_map = struct.unpack('<H', g.read(ds + screen, 2))[0] == 1
            for n in range(labels.SLOTS):
                slot = g.read(at + n * labels.SIZE, labels.SIZE)
                if not slot[0] or not on_map:
                    continue
                thing = struct.unpack_from('<H', slot, 6)[0]
                x, y = struct.unpack('<hh', g.read(ds + things + thing * size + feet, 4))
                colour = [v << 2 | v >> 4 for v in labels._dac(g, header)[slot[4] * 3:slot[4] * 3 + 3]]
                log.write(json.dumps(dict(t=now, slot=n, number=slot[0], thing=thing, w=slot[1], h=slot[2], up=slot[3],
                                          feet=[x - view[0], y - view[1]], ink=colour, mask=slot[8:].hex())) + '\n')
            time.sleep(.01)
    print(out)


def tsr(g):
    """The helper's header (its segment's start, a linear address)."""
    from dsloader import freeze
    return freeze.find_header(g.read(0, 0x100000))


def dots(mask, w, h):
    rows = np.frombuffer(bytes.fromhex(mask), np.uint8).reshape(-1, labels.ROW)
    return np.argwhere(np.unpackbits(rows, axis=1, bitorder='little')[:h, :w])


def best(frame, ink, t):
    """The largest share of text T's dots, INK (rows and columns) in its colour and their dark edge, found at one place of FRAME.
    The edge is asked for too: light dots alone turn up in the panels' words."""
    import cv2      # (pip install opencv-python-headless)
    held, size = {(y + 1, x + 1) for y, x in ink}, ((t['h'] + 2) * SCALE, (t['w'] + 2) * SCALE)
    edge = {(y + dy, x + dx) for y, x in held for dy in (-1, 0, 1) for dx in (-1, 0, 1)} - held
    light = cv2.inRange(frame, *(np.clip(np.array(t['ink']) + d, 0, 255).astype(float) for d in (-40, 40)))
    dark = cv2.inRange(frame, (0, 0, 0), (70, 70, 70))
    found = []
    for near, wanted in ((light, held), (dark, edge)):
        mask = np.zeros(size, np.float32)
        for y, x in wanted:
            mask[y * SCALE + 1, x * SCALE + 1] = 1 / 255
        found.append(cv2.matchTemplate(near.astype(np.float32), mask, cv2.TM_CCORR) / len(wanted))
    return float(np.minimum(*found).max())


def measure(path, cut):
    seen = {}
    for line in open(path.rsplit('.', 1)[0] + '.jsonl'):
        r = json.loads(line)
        seen.setdefault((r['slot'], r['number'], r['mask']), []).append(r)
    texts = [dict(rs[0], first=int(rs[0]['t'] * FPS) + 3, last=int(rs[-1]['t'] * FPS) - 7) for rs in seen.values()]
    video = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', path, '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'],
                             stdout=subprocess.PIPE)
    shares, n = {}, 0
    if cut:
        os.makedirs(cut, exist_ok=True)
    while len(data := video.stdout.read(W * H * 3)) == W * H * 3:
        up = [t for t in texts if t['first'] <= n <= t['last']]
        if up:
            frame = np.frombuffer(data, np.uint8).reshape(H, W, 3)
            for t in up:
                share = best(frame, dots(t['mask'], t['w'], t['h']), t)
                shares.setdefault(id(t), []).append(share)
                if cut and share < WHOLE:
                    from PIL import Image
                    Image.fromarray(frame).save(os.path.join(cut, f'{n:05d}-thing{t["thing"]}.png'), compress_level=1)
        n += 1
    total = whole = gone = 0
    for t in texts:
        got = shares.get(id(t))
        if not got:
            continue
        total += len(got)
        whole += sum(s >= WHOLE for s in got)
        gone += sum(s < .7 for s in got)
        print(f'{t["first"] / FPS:6.1f}s over {t["thing"]:3d}, {t["w"]:3d} wide, feet at {t["feet"]}: {len(got)} frames, '
              f'{sum(s >= WHOLE for s in got)} whole, least {min(got):.0%}')
    print(f'{total} frames of {len(shares)} texts: {whole} whole, {total - whole - gone} cut, {gone} (nearly) gone')


if __name__ == '__main__':
    words = [w for w in sys.argv[1:] if w != '--rav']
    if words[:1] == ['film']:
        film('--rav' in sys.argv, words[1], float(words[2]))
    elif words[:1] == ['measure']:
        measure(words[1], words[2] if len(words) > 2 else None)
    else:
        sys.exit(__doc__)
