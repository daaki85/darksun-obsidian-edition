# ravkitsweep.py [N...]: Wake of the Ravager's creation screen driven for each character of kitspecs.SPECS (or
# those numbered N), as kitsweep.py does Shattered Lands': from VIEW CHARACTER (the roster's) with a member in slot
# 1 and slot 2 (SWEEP_SLOT) empty, NEW there, the race by the portrait, the classes, the sphere, the kit; a grab of the
# creation screen, DONE and its picks (spells, powers, the weapon window: told apart by reference crops in
# $WORK/ravref), grabs of View Character, the inventory and Effects, the sheet and the dice log's lines to
# $WORK/sweep/rav/NN-label.* (SWEEP_OUT: elsewhere); then DROP (SWEEP_KEEP=1: kept, for a party; SWEEP_SLOT 2, 3
# or 4 the roster's slot it is made in, 2 by default). The game from ravstart.sh (RAV_LOADER=1 RAV_MENU=1) with ravdice.py
# attached before NEW (the kits rule). Coordinates are the game's 320x200 pixels (ravclick.py's).
import os, sys, json, time, struct, subprocess, argparse
PT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, PT); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game
from kitspecs import SPECS, CLASS_Y, portrait_clicks
from PIL import Image, ImageChops, ImageStat
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest'); os.environ.setdefault('DISPLAY', ':55')
PID = int(open(os.path.join(WORK, 'rav.pid')).read())
g = connect(argparse.Namespace(pid=PID, host_base=None)); ds = game.find_data_segment(g)
OUT = os.environ.get('SWEEP_OUT') or os.path.join(WORK, 'sweep', 'rav'); os.makedirs(OUT, exist_ok=True)
REF = os.path.join(WORK, 'ravref')
DICE = os.environ.get('RAV_DICE', os.path.join(WORK, 'ravdice.txt'))
WIN = subprocess.run(['xdotool', 'search', '--pid', str(PID)], capture_output=True, text=True).stdout.split()[-1]


def pointer():
    return struct.unpack('<HH', g.read(ds * 16 + 0xA109, 4))


def click(x, y, how='left', wait=1.3):
    for _ in range(15):
        px, py = pointer()
        if abs(px - x) <= 1 and abs(py - y) <= 1:
            break
        subprocess.run(['xdotool', 'mousemove_relative', '--', str(int((x - px) * 0.9)), str(int((y - py) * 1.4))]); time.sleep(0.25)
    b = '3' if how == 'right' else '1'
    subprocess.run(['xdotool', 'mousedown', b]); time.sleep(0.3); subprocess.run(['xdotool', 'mouseup', b])
    time.sleep(wait)


def key(k, wait=2):
    subprocess.run(['xdotool', 'key', '--window', WIN, k]); time.sleep(wait)


def grab(path=None):
    p = path or os.path.join(OUT, 'now.png')
    subprocess.run(['import', '-window', WIN, p])
    return Image.open(p).convert('RGB').resize((320, 200), Image.NEAREST)


def creation():
    off, seg = struct.unpack('<HH', g.read(ds * 16 + 0x1429, 4))
    s = g.read(seg * 16 + off, 0x42)
    return {'race': s[0x12], 'classes': list(s[0x1B:0x1E]), 'kit': s[0x3D], 'sphere2': s[0x3F] & 7}


def matches(im, name):
    p = os.path.join(REF, name + '.png')
    if not os.path.exists(p):
        return False
    box = json.load(open(p + '.box'))
    d = ImageStat.Stat(ImageChops.difference(im.crop(tuple(box)), Image.open(p).convert('RGB'))).mean
    return sum(d) / 3 < 8


ORDER = ('psi', 'spell', 'more', 'weapon', 'view', 'create', 'menu')


def screen(im):
    return next((n for n in ORDER if matches(im, n)), '?')


WEAPON_TRIES = {'brute': [(211, 100), (245, 100)], 'spellarcher': [(109, 100), (143, 100), (177, 100)]}
PSI_NEXT = tuple(int(v) for v in os.environ.get('RAV_PSI_NEXT', '117,140').split(','))   # (the pop-up's discipline button)
WEAPON_ORDER = [(75, 32), (109, 32), (143, 32), (177, 32), (211, 32), (245, 32), (75, 66), (109, 66)]
P = {k: float(os.environ.get('RAV_' + k.upper(), d)) for k, d in ()}


SLOT, NEW = {2: ((120, 56), (160, 57)), 3: ((70, 127), (105, 117)), 4: ((120, 127), (157, 117))}[int(os.environ.get('SWEEP_SLOT', '2'))]   # (the roster's slots, and NEW on the menu a right-click opens)


def make(spec):
    n, label, race, female, classes, kit, extra = spec
    tag = f'{n:02d}-{label}'; log = []
    dice0 = os.path.getsize(DICE)
    if screen(grab()) != 'view':
        raise SystemExit(tag + ': not on VIEW CHARACTER at the start')
    sx, sy = SLOT
    click(sx, sy, 'right'); click(*NEW, wait=4)
    if screen(grab()) != 'create':
        raise SystemExit(tag + ': NEW did not open the creation screen')
    for _ in range(portrait_clicks(race, female)):
        click(40, 60, wait=1.5)
    c = creation(); log.append(('after portrait', c))
    for k in [k for k in c['classes'] if k and k not in classes]:
        click(255, CLASS_Y[k])
    for k in classes:
        if k not in creation()['classes']:
            click(255, CLASS_Y[k])
    # (the screen starts with nothing chosen, 2026-12-06: a priest's sphere, the kit's row and a
    # discipline are each clicked, and DONE does nothing without them)
    if any(k in (1, 2, 7) for k in classes):
        click(240, 130 if extra == 'water' else 106)  # WATER, or AIR
    click(234, 138); click(250, 106 + 8 * kit)  # KITS, then the kit's row (NO KIT for 0)
    click(260, 138)  # VIEW PSIONICS
    if 6 not in classes:
        click(250, 106)  # P-KINESIS (a psionicist has all three)
    if extra == 'sphere2':
        click(234, 138); click(240, 122)  # VIEW SPHERES, then FIRE
    c = creation(); log.append(('made', c))
    grab(os.path.join(OUT, tag + '-create.png'))
    if extra == 'sphere2':
        click(234, 138); grab(os.path.join(OUT, tag + '-create-kit.png'))
    click(271, 182, wait=3)
    tries = WEAPON_TRIES.get(label, []) + WEAPON_ORDER; wi = 0; seen = []
    for step in range(80):
        prev = im if step else None
        im = grab(); s = screen(im); seen.append(s)
        if os.environ.get('SWEEP_STEPS'):
            im.save(os.path.join(OUT, f'{tag}-step{step:02d}-{s}.png'))
        if s == 'view':
            break
        if s == 'psi':
            # (a discipline with no power left to pick: its button shows the next, as kitsweep.py's)
            if prev is not None and ImageStat.Stat(ImageChops.difference(im, prev)).mean == [0.0, 0.0, 0.0]:
                click(*PSI_NEXT, wait=2)
            click(121, 62, wait=2)
        elif s == 'spell':
            click(113, 72, wait=2)
        elif s == 'more':
            click(112, 92, wait=2)
        elif s == 'weapon':
            if wi >= len(tries):
                break
            click(*tries[wi], wait=2.5); wi += 1
        elif s == 'create':
            im.save(os.path.join(OUT, tag + '-stuck-create.png')); break
        else:
            im.save(os.path.join(OUT, f'{tag}-unknown-{step}.png')); time.sleep(2)
            if step > 3 and seen[-3:] == ['?'] * 3:
                break
    log.append(('done screens', seen))
    grab(os.path.join(OUT, tag + '-view.png'))
    click(75, 171, wait=3); grab(os.path.join(OUT, tag + '-inventory.png'))
    click(170, 188, wait=3); click(121, 171, wait=3); grab(os.path.join(OUT, tag + '-effects.png'))
    click(47, 171, wait=3)
    info = {'spec': spec, 'log': log}
    for tool, args in (('ravkits.py', ['show']), ('ravitems.py', ['1']), ('ravspecs.py', []), ('ravfirst.py', ['1'])):
        try:
            info[tool] = subprocess.run(['python3', os.path.join(PT, tool)] + args, capture_output=True, text=True, timeout=90).stdout
        except Exception as e:
            info[tool] = repr(e)
    with open(DICE, 'rb') as f:
        f.seek(dice0); info['dice'] = f.read().decode('latin-1')
    json.dump(info, open(os.path.join(OUT, tag + '.json'), 'w'), indent=1)
    if not os.environ.get('SWEEP_KEEP'):
        click(120, 56, 'right', wait=2); click(170, 69, wait=2); click(170, 57, wait=3)
        grab(os.path.join(OUT, tag + '-dropped.png'))
    return info


if __name__ == '__main__':
    want = [int(a) for a in sys.argv[1:]]
    for spec in SPECS:
        if not want or spec[0] in want:
            i = make(spec)
            print(spec[1], i['log'][-2:], flush=True)
