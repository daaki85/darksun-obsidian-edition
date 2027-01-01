"""compose.py clip NAME... | card NAME...: the tutorial's pieces: each editor clip with its caption strip, and its chapter card.
Pieces go to /tmp/film/piece/. join.py puts them together with the music."""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
F = '/tmp/trailer/fonts/'; RAW = '/tmp/film/raw/'; OUT = '/tmp/film/piece/'; os.makedirs(OUT, exist_ok=True)
SAND, GOLD, DARK = (240, 206, 150), (206, 142, 62), (19, 16, 34)
CHAPTERS = {'blank': 'A new map', 'newmap': 'A new map', 'land': 'Build the land', 'person': 'People and quest items', 'talk': 'Talk and quest scripting',
    'raiders': 'Someone to fight', 'chief': 'Stats, class, powers and gear', 'treasure': 'Treasure', 'trigger': 'Triggers',
    'quest': 'The Journal', 'door': 'A way in', 'check': 'Check, save and test', 'play': 'Play it', 'more': 'More to try', 'stock': 'More to try', 'wake': 'More to try'}
# (a menu or window not yet drawn again, left out)
CUTS = {'newmap': [(4.27, 4.37), (5.47, 5.64)], 'blank': [(6.27, 6.58)], 'land': [(47.07, 48.98)], 'chief': [(2.42, 3.82)]}
ENC = ['-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', '-an']
def font(n, s): return ImageFont.truetype(F+n+'.ttf', s)
def stills(name):
    """[(from, to)]: where nothing on a take moves for 0.8 seconds or more"""
    p = f'{RAW}{name}.still.json'
    if not os.path.exists(p) or os.path.getmtime(p) < os.path.getmtime(f'{RAW}{name}.mkv'):
        log = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{RAW}{name}.mkv', '-vf', 'scale=800:-1,freezedetect=n=0.0005:d=0.8', '-f', 'null', '-'], capture_output=True, text=True).stderr
        starts, ends = ([float(x) for x in re.findall(rf'freeze_{w}: ([\d.]+)', log)] for w in ('start', 'end')); json.dump(list(zip(starts, ends)), open(p, 'w'))
    return json.load(open(p))
def reading(text): return .8 + len(text)/15
def tighten(name, marks):
    """waits taken out: under each caption the picture stands still no longer than reading it needs"""
    marks.sort(key=lambda m: m[1]); _, to = timeline(marks); says = [m for m in marks if m[0] == 'say']; end = next(m[1] for m in marks if m[0] == 'end'); out = []
    for m, nxt in zip(says, [n[1] for n in says[1:]]+[end]):
        spare = to(nxt) - to(m[1]) - reading(m[2])
        rest = [(max(a, m[1]), min(b, nxt)) for a, b in stills(name)]; rest = sorted((r for r in rest if r[1]-r[0] > .7 and abs(to(r[1])-to(r[0])-(r[1]-r[0])) < .01), key=lambda r: r[0]-r[1])
        level = max((r[1]-r[0] for r in rest), default=0)
        while level > .8 and sum(max(0, b-a-level) for a, b in rest) < spare: level -= .02  # (the long ones down to one length, never under 0.8)
        out += [(a+level-.2, b-.2) for a, b in rest if b-a-level > .05]
    return out
def strip(text, chapter, path):
    im = Image.new('RGB', (1920, 120), DARK); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1920, 2), fill=(70, 58, 100))
    f = font('AlegreyaSans-500', 24); d.text((960, 24), chapter, font=f, fill=GOLD, anchor='mm')
    s = 50
    while (f := font('AlegreyaSans-700', s)).getlength(text) > 1860: s -= 1
    d.text((960, 74), text, font=f, fill=SAND, anchor='mm'); im.save(path)
def timeline(marks):
    """[(from, to, speed)] and a function from the clip's time to the film's"""
    end = next(m[1] for m in marks if m[0] == 'end'); segs, at, fast = [], 0, 1
    for m in marks:
        if m[0] == 'speed': segs.append((at, m[1], fast)); at, fast = m[1], m[2]
    segs.append((at, end, fast)); segs = [s for s in segs if s[1]-s[0] > .02]
    return segs, lambda t: sum((min(t, b)-a)/f for a, b, f in segs if t > a)
def zoomed(marks, to):
    """the picture at 1920x960, grown where the clip asks (half a second each way)"""
    zs = [(to(m[1]), *m[2:]) for m in marks if m[0] == 'zoom']
    if not zs: return 'scale=1920:960:flags=lanczos,'
    z = x = y = None; was = (1, .5, .5); ez = ['1']; ex = []; ey = []
    k = lambda t: f'(3*pow(clip((t-{t:.3f})/.6,0,1),2)-2*pow(clip((t-{t:.3f})/.6,0,1),3))'
    x0, y0 = zs[0][2]*1.2, zs[0][3]*1.2; ex, ey = [f'{x0:.1f}'], [f'{y0:.1f}']
    for t, by, cx, cy in zs:
        ez.append(f'({by-was[0]:.3f})*{k(t)}'); was = (by,); cx, cy = cx*1.2, cy*1.2
        if abs(cx-x0)+abs(cy-y0) > 1: ex.append(f'({cx-x0:.1f})*{k(t)}'); ey.append(f'({cy-y0:.1f})*{k(t)}'); x0, y0 = cx, cy
    e = 'max(1,' + '+'.join(ez) + ')'; cx, cy = '('+'+'.join(ex)+')', '('+'+'.join(ey)+')'
    lim = lambda c, full: f"'clip({c}*({e})-{full//2},0,{full}*(({e})-1))'"
    return f"scale=w='2*trunc(960*({e})+.01)':h='2*trunc(480*({e})+.01)':eval=frame:flags=bicubic,crop=1920:960:{lim(cx,1920)}:{lim(cy,960)},setsar=1,"
def clip(name):
    marks = json.load(open(RAW+name+'.json'))
    for a, b in CUTS.get(name, ()): marks += [['speed', a, 60], ['speed', b, 1]]
    for a, b in tighten(name, marks): marks += [['speed', a, 60], ['speed', b, 1]]
    marks.sort(key=lambda m: m[1]); segs, to = timeline(marks); total = to(segs[-1][1]); says = [(to(m[1]), m[2]) for m in marks if m[0] == 'say']
    lines = ['ffconcat version 1.0']
    for i, (t, text) in enumerate(says):
        p = f'{OUT}{name}-{i}.png'; strip(text, CHAPTERS[name], p)
        a = 0 if i == 0 else t; b = says[i+1][0] if i+1 < len(says) else total; lines += [f'file {p}', f'duration {b-a:.3f}']
    lines.append(f'file {p}'); open(f'{OUT}{name}.txt', 'w').write('\n'.join(lines))
    parts = ''.join(f'[0:v]trim={a:.3f}:{b:.3f},setpts=(PTS-STARTPTS)/{f}[s{i}];' for i, (a, b, f) in enumerate(segs))
    graph = parts + ''.join(f'[s{i}]' for i in range(len(segs))) + f'concat=n={len(segs)}:v=1,fps=30,{zoomed(marks, to)}format=yuv444p[v];[1:v]fps=30,format=yuv444p[c];[v][c]vstack=shortest=1[o]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', RAW+name+'.mkv', '-safe', '0', '-f', 'concat', '-i', f'{OUT}{name}.txt', '-filter_complex', graph, '-map', '[o]', '-t', f'{total:.3f}', *ENC, f'{OUT}{name}.mp4'], check=True)
    print(name, round(total, 1), 's', len(says), 'captions')
def title(im, big, small=None, y=500):
    from PIL import ImageFilter
    im = im.convert('RGB').filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v*.38)); d = ImageDraw.Draw(im)
    s = 110
    while (f := font('MarcellusSC-400', s)).getlength(big) > 1760: s -= 2
    d.text((960, y), big, font=f, fill=SAND, anchor='mm', stroke_width=3, stroke_fill=(16, 10, 6))
    if small: d.text((960, y+110), small, font=font('AlegreyaSans-700', 50), fill=(255, 255, 255), anchor='mm', stroke_width=2, stroke_fill=(16, 10, 6))
    return im
def card(name, secs=1.5):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{OUT}{name}.mp4', '-frames:v', '1', f'{OUT}{name}-first.png'], check=True)
    title(Image.open(f'{OUT}{name}-first.png'), CHAPTERS[name]).save(f'{OUT}{name}-card.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-t', str(secs), '-i', f'{OUT}{name}-card.png', '-vf', f'fade=in:0:8,fade=out:{int(secs*30)-6}:6', *ENC, f'{OUT}{name}-card.mp4'], check=True)
if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[sys.argv[1]](n)
