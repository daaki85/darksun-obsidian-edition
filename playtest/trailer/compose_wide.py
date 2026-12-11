"""compose_wide.py [N...]: each segment of spec_wide.S to /tmp/trailer/seg/NN.mp4 (1920x1080 30 fps), then video.mp4."""
import subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import card, spec_wide as spec
from PIL import Image, ImageDraw
R, OUT = '/tmp/trailer/raw/', '/tmp/trailer/seg/'
FADE = 0.3
def run(cmd): subprocess.run(cmd, check=True)
def cap_png(i, lines, pos):
    p = OUT + 'cap%02d.png' % i
    if pos == 'top': card.shadowed(lines, p, y=48, band='top', sizes=[56] * len(lines))
    elif pos == 'topleft': topleft(lines, p)
    else: card.shadowed(lines, p, sizes=[56] * len(lines))
    return p
def topleft(lines, p):
    from PIL import ImageFilter
    img = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    f = card.font('MarcellusSC-400', 52)
    for i in range(0, 200):
        a = min(200, int(200 * (200 - i) / 90))
        d.line([(0, i), (1220, i)], fill=(0, 0, 0, max(0, a - max(0, (i * 0)))))
    # fade the band's right end
    band = img.copy(); m = Image.new('L', (1920, 1080), 0); md = ImageDraw.Draw(m)
    for x in range(0, 1220): md.line([(x, 0), (x, 200)], fill=255 if x < 1000 else int(255 * (1220 - x) / 220))
    img = Image.composite(band, Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)), m)
    sh = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    tx = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); td = ImageDraw.Draw(tx)
    y = 46
    for l in lines:
        sd.text((73, y + 4), l, font=f, fill=(0, 0, 0, 255)); td.text((70, y), l, font=f, fill=card.SAND + (255,)); y += 66
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(4))); img = Image.alpha_composite(img, tx); img.save(p)
def labels_png(i, labels):
    p = OUT + 'lab%02d.png' % i
    img = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    f = card.font('MarcellusSC-400', 44)
    for (cx, t) in zip((480, 1440), labels):
        w = d.textbbox((0, 0), t, font=f)[2]
        d.text((cx - w // 2 + 2, 92), t, font=f, fill=(0, 0, 0, 255)); d.text((cx - w // 2, 90), t, font=f, fill=card.SAND + (255,))
    img.save(p); return p
def seg(i, s):
    kind, src, st, dur, lines, pos, ex = s
    out = OUT + '%02d.mp4' % i
    fade = 'fade=t=in:d=%s,fade=t=out:st=%s:d=%s' % (FADE, dur - FADE, FADE)
    capf = ''
    inputs = []
    if kind == 'card':
        inputs = ['-f', 'lavfi', '-t', str(dur), '-i', 'color=c=black:s=1920x1080:r=30', '-loop', '1', '-t', str(dur), '-i', '/tmp/trailer/cards/%s.png' % src]
        fc = '[1:v]format=rgba,fade=t=in:st=0.5:d=1.2:alpha=1,fade=t=out:st=%s:d=1:alpha=1[c];[0:v][c]overlay,format=yuv420p[v]' % (dur - 1.2)
    else:
        if kind == 'game':
            inputs = ['-ss', str(st), '-t', str(dur), '-i', R + src + '.mkv']
            base = '[0:v]fps=30,scale=1920:1080:flags=neighbor,setsar=1[b]'
        elif kind == 'ui':
            inputs = ['-ss', str(st), '-t', str(dur), '-i', R + src + '.mkv']
            base = '[0:v]fps=30,scale=-2:1080:flags=lanczos,pad=1920:1080:(ow-iw)/2:0:color=0x1c1a24,setsar=1[b]'
        else:  # split
            a, b = src
            inputs = ['-ss', str(st), '-t', str(dur), '-i', R + a + '.mkv', '-ss', str(st), '-t', str(dur), '-i', R + b + '.mkv']
            base = ('[0:v]fps=30,scale=930:698:flags=lanczos[l];[1:v]fps=30,scale=930:698:flags=lanczos[r];'
                    'color=c=0x14110f:s=1920x1080:r=30:d=%s[bg];[bg][l]overlay=20:160[t];[t][r]overlay=970:160,setsar=1[b]' % dur)
        n = len(inputs) // 6 if kind == 'split' else 1
        layers = ['[b]']
        fc = base
        k = n
        extra_in = []
        if ex.get('labels'):
            extra_in += ['-loop', '1', '-t', str(dur), '-i', labels_png(i, ex['labels'])]
            fc += ';[b][%d:v]overlay[b2]' % k; k += 1; cur = '[b2]'
        else: cur = '[b]'
        if lines:
            extra_in += ['-loop', '1', '-t', str(dur), '-i', cap_png(i, lines, pos)]
            fc += ';[%d:v]format=rgba,fade=t=in:st=0.4:d=0.5:alpha=1,fade=t=out:st=%s:d=0.5:alpha=1[cp];%s[cp]overlay[b3]' % (k, max(dur - 0.8, 0.9), cur)
            cur = '[b3]'
        fc += ';%s%s,format=yuv420p[v]' % (cur, fade)
        inputs += extra_in
    run(['ffmpeg', '-loglevel', 'error', '-y'] + inputs + ['-filter_complex', fc, '-map', '[v]', '-t', str(dur), '-r', '30', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-an', out])
only = [int(a) for a in sys.argv[1:]]
for i, s in enumerate(spec.S):
    if not only or i in only:
        seg(i, s); print('seg', i, s[1])
with open(OUT + 'list.txt', 'w') as f:
    for i in range(len(spec.S)): f.write("file '%02d.mp4'\n" % i)
run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', OUT + 'list.txt', '-c', 'copy', '/tmp/trailer/video.mp4'])
print('video done')
