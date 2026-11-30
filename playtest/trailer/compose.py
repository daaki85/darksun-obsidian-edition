"""compose.py: build the trailer from the raw clips. Each segment -> seg/NN.mp4 (1920x1080, 60 fps),
then concatenated, the music bed mixed under it, out/trailer.mp4."""
import os, subprocess, sys, json
sys.path.insert(0, os.path.dirname(__file__))
import card

T = '/tmp/trailer'
RAW = T + '/raw'
SEG = T + '/seg'
CARDS = T + '/cards'
os.makedirs(SEG, exist_ok=True)
os.makedirs(CARDS, exist_ok=True)
FPS = 60
ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', '-r', str(FPS)]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(' '.join(cmd)); print(r.stderr[-3000:]); sys.exit(1)


MODE = os.environ.get('TRAILER_MODE', 'crt')   # crt: 4:3 as on a monitor; exact: square pixels, 5x


def size_of(path):
    w, h = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries',
                                    'stream=width,height', '-of', 'csv=p=0', path]).decode().split(',')
    return int(w), int(h)


def game_pixels(path):
    """filter text turning a raw clip back into the game's own 320x200 pixels: DOSBox's 320x240 window
    repeats every sixth row (5, 11, 17...), so row Y is the window's floor(1.2 Y); the sequel's 640x480 grab
    is each pixel twice across and 2.4 times down."""
    w, h = size_of(path)
    if (w, h) == (640, 480):
        e = 'p(2*X,floor((Y+0.5)*2.4))'
    elif (w, h) == (320, 240):
        e = 'p(X,floor(Y*1.2))'
    else:
        raise ValueError(path)
    return f"format=gbrp,geq=r='r_{e}':g='g_{e}':b='b_{e}'".replace("r_p(", "r(").replace("g_p(", "g(").replace("b_p(", "b(") + ',crop=320:200:0:0,'


def to_screen(w, h):
    """filter text: 320x200 game pixels -> W x H (4:3 in crt mode): whole pixels across, the height
    stretched smoothly (crt), or whole pixels both ways (exact)."""
    if MODE == 'exact':
        return f'scale={w}:{h}:flags=neighbor'
    return f'scale={w}:{h * 5 // 6}:flags=neighbor,scale={w}:{h}:flags=bicubic'


def game_chain(src_label, path, crop=None):
    """filter text: a raw game clip -> 1920x1080 with the blurred pillars. CROP [x, y, w, h] (4:3, in
    the 320x240 picture): that part only, a close-up."""
    pre = game_pixels(path)
    if crop:
        pre += 'crop=%d:%d:%d:%d,scale=320:200:flags=neighbor,' % (crop[2], round(crop[3] / 1.2), crop[0], round(crop[1] / 1.2))
    fw, fh, ox, oy = (1600, 1000, 160, 40) if MODE == 'exact' else (1280, 960, 320, 60)
    return (f'[{src_label}]{pre}setsar=1,split[a][b];'
            f'[a]scale=1920:1440:flags=bilinear,crop=1920:1080,gblur=sigma=24,eq=brightness=-0.32:saturation=0.55[bg];'
            f'[b]{to_screen(fw, fh)}[fg];'
            f'[bg][fg]overlay={ox}:{oy}[v0]')


def caption_png(name, lines, pos):
    out = f'{CARDS}/{name}.png'
    if pos == 'bottom':
        card.shadowed(lines, out)
    elif pos == 'top':
        card.shadowed(lines, out, y=48, band='top')
    elif pos == 'centre':
        card.shadowed(lines, out, y=470, band=False)
    return out


def segment(i, s):
    out = f'{SEG}/{i:02d}.mp4'
    dur = s['dur']
    kind = s['kind']
    inputs = []
    if kind == 'game':
        inputs += ['-ss', str(s['at']), '-t', str(dur), '-i', f"{RAW}/{s['src']}"]
        f = game_chain('0:v', f"{RAW}/{s['src']}", s.get('crop'))
    elif kind == 'split':
        inputs += ['-ss', str(s['at_a']), '-t', str(dur), '-i', f"{RAW}/{s['a']}",
                   '-ss', str(s['at_b']), '-t', str(dur), '-i', f"{RAW}/{s['b']}"]
        lab = f'{CARDS}/split_labels.png'
        if not os.path.exists(lab):
            from PIL import Image, ImageDraw
            img = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
            fo = card.font('MarcellusSC-400', 46)
            for x0, t, c in ((0, 'Original', (170, 160, 150)), (960, 'Obsidian Edition', card.SAND)):
                w = d.textbbox((0, 0), t, font=fo)[2]
                d.text((x0 + (960 - w) // 2, 120), t, font=fo, fill=c + (255,))
            img.save(lab)
        inputs += ['-loop', '1', '-t', str(dur), '-i', lab]
        f = ('color=c=0x0c0a09:s=1920x1080:r=60[bg];'
             f'[0:v]{game_pixels(RAW + "/" + s["a"])}setsar=1,{to_screen(948, 711)}[l];[1:v]{game_pixels(RAW + "/" + s["b"])}setsar=1,{to_screen(948, 711)}[r];'
             '[bg][l]overlay=6:195:shortest=1[t1];[t1][r]overlay=966:195[t2];[t2][2:v]overlay=0:0[v0]')
    elif kind == 'ui':
        inputs += ['-ss', str(s['at']), '-t', str(dur), '-i', f"{RAW}/{s['src']}"]
        f = ('[0:v]setsar=1,split[a][b];[a]scale=1920:1134,crop=1920:1080,gblur=sigma=24,eq=brightness=-0.35[bg];'
             '[b]scale=1828:1080:flags=lanczos[fg];[bg][fg]overlay=46:0[v0]')
    elif kind == 'black':
        f = f'color=c=black:s=1920x1080:r=60:d={dur}[v0]'
    else:
        raise ValueError(kind)
    n = len([x for x in inputs if x == '-i'])
    last = 'v0'
    for j, cap in enumerate(s.get('caps', [])):
        png = caption_png(f'c{i:02d}_{j}', cap['lines'], cap.get('pos', 'bottom'))
        st, en = cap.get('st', 0.3), cap.get('en', dur - 0.2)
        inputs += ['-loop', '1', '-t', str(dur), '-i', png]
        f += (f';[{n}:v]format=rgba,fade=in:st={st}:d=0.45:alpha=1,fade=out:st={en - 0.45}:d=0.45:alpha=1[c{j}]'
              f';[{last}][c{j}]overlay=0:0:shortest=1[v{j + 1}]')
        last = f'v{j + 1}'
        n += 1
    if 'card' in s:   # a full title card image over everything
        inputs += ['-loop', '1', '-t', str(dur), '-i', s['card']]
        cst, cen = s.get('card_st', 0.2), s.get('card_en', dur - 0.3)
        f += (f';[{n}:v]format=rgba,fade=in:st={cst}:d=0.6:alpha=1,fade=out:st={cen - 0.6}:d=0.6:alpha=1[cd]'
              f';[{last}][cd]overlay=0:0:shortest=1[vc]')
        last = 'vc'; n += 1
    speed = s.get('speed', 1)
    post = f'fps={FPS},'
    if speed != 1:
        post = f'setpts=PTS/{speed},fps={FPS},'
    fin = s.get('fade_in', 0); fout = s.get('fade_out', 0)
    if fin: post += f'fade=in:st=0:d={fin},'
    if fout: post += f'fade=out:st={dur / speed - fout}:d={fout},'
    post += 'format=yuv420p'
    f += f';[{last}]{post},trim=duration={dur / speed}[out]'
    run(['ffmpeg', '-y', '-loglevel', 'error'] + inputs + ['-filter_complex', f, '-map', '[out]', '-an'] + ENC + [out])
    return out, dur / speed


if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    only = set(int(x) for x in sys.argv[2:])
    files = []; total = 0
    for i, s in enumerate(spec['segments']):
        out = f'{SEG}/{i:02d}.mp4'
        if not only or i in only:
            out, d = segment(i, s)
        d = s['dur'] / s.get('speed', 1)
        print(f'{i:02d} {total:6.2f} +{d:.2f} {s.get("note", "")}', flush=True)
        files.append(out); total += d
    with open(f'{SEG}/list.txt', 'w') as fh:
        for fn in files:
            fh.write(f"file '{fn}'\n")
    run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{SEG}/list.txt', '-c', 'copy', f'{T}/video.mp4'])
    print('total', total)
