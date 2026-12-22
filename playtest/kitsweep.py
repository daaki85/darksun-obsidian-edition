# kitsweep.py [N...]: Shattered Lands' creation screen driven for each character of kitspecs.SPECS (or those
# numbered N): from VIEW CHARACTER with a member in slot 1 and slot 2 empty, NEW in slot 2, the race by the
# portrait, the classes, the sphere, the kit; a shot of the creation screen, DONE and its picks (spells, the
# weapon window, powers: told apart by reference crops in $WORK/ref), shots of View Character, the inventory
# and Effects, the member's sheet, items and dice-log lines to $WORK/sweep/sl/NN-label.*; then DROP.
import os, sys, json, time
from kitdrive import *
from kitspecs import SPECS, CLASS_Y, portrait_clicks
from PIL import Image, ImageChops, ImageStat
OUT = os.path.join(WORK, 'sweep', 'sl'); os.makedirs(OUT, exist_ok=True)
REF = os.path.join(WORK, 'ref')
BOXES = {'weapon': (205, 166, 250, 186), 'psi': (185, 134, 220, 146), 'view': (100, 8, 220, 30),
         'effects': (100, 8, 220, 30), 'create': (255, 150, 305, 192), 'spell': None, 'more': None}


def grab(path='/tmp/playtest/sweep/now.png'):
    shot(path); return Image.open(path).convert('RGB')


def matches(im, name):
    p = os.path.join(REF, name + '.png')
    if not os.path.exists(p):
        return False
    ref = Image.open(p).convert('RGB'); box = json.load(open(p + '.box')) if os.path.exists(p + '.box') else BOXES[name]
    d = ImageStat.Stat(ImageChops.difference(im.crop(tuple(box)), ref)).mean
    return sum(d) / 3 < 6


def screen(im):
    for n in ('psi', 'spell', 'more', 'weapon', 'view', 'effects', 'create'):
        if matches(im, n):
            return n
    return '?'


WEAPON_TRIES = {'brute': [(211, 100), (245, 100)], 'spellarcher': [(105, 100), (143, 100), (177, 100)]}
WEAPON_ORDER = [(72, 35), (109, 35), (143, 35), (177, 35), (211, 35), (245, 35), (72, 66), (109, 66)]


SLOT = int(os.environ.get('SWEEP_SLOT', '2'))  # (the party slot made in, 2-4; SWEEP_KEEP=1: not dropped)
PX, PY = {2: (112, 52), 3: (64, 112), 4: (112, 112)}[SLOT]


def make(spec):
    n, label, race, female, classes, kit, extra = spec
    tag = f'{n:02d}-{label}'; log = []
    dice0 = os.path.getsize(os.path.join(WORK, 'dice.txt'))
    if screen(grab()) != 'view':
        raise SystemExit(tag + ': not on VIEW CHARACTER at the start')
    click(PX, PY, 'right'); click(PX + 46, PY + 5, wait=4)
    if screen(grab()) != 'create':
        raise SystemExit(tag + ': NEW did not open the creation screen')
    for _ in range(portrait_clicks(race, female)):
        click(40, 60, wait=1.3)
    c = creation(); log.append(('after portrait', c))
    for k in [k for k in c['classes'] if k and k not in classes]:
        click(250, CLASS_Y[k])
    for k in classes:
        if k not in creation()['classes']:
            click(250, CLASS_Y[k])
    # (the screen starts with nothing chosen, 2026-12-06: a priest's sphere, the kit's row and a
    # discipline are each clicked, and DONE does nothing without them)
    if any(k in (1, 2, 7) for k in classes):
        click(240, 129 if extra == 'water' else 105)  # WATER, or AIR
    click(232, 138); click(240, 106 + 8 * kit)  # KITS, then the kit's row (NO KIT for 0)
    click(240, 138, wait=2)  # VIEW PSIONICS
    if 6 not in classes:
        click(250, 106, wait=2)  # P-KINESIS (a psionicist has all three)
    if extra == 'sphere2':
        click(232, 138, wait=2)  # VIEW SPHERES: the spheres' list
        click(240, 121, wait=2)  # FIRE, the second sphere
        if not creation()['sphere2']:
            click(240, 121, wait=2)
    c = creation(); log.append(('made', c))
    shot(os.path.join(OUT, tag + '-create.png'))
    if extra == 'sphere2':  # the kit page again for the shot
        click(232, 138); shot(os.path.join(OUT, tag + '-create-kit.png'))
    click(278, 182, wait=3)
    tries = WEAPON_TRIES.get(label, []) + WEAPON_ORDER; wi = 0; seen = []; im = None
    for step in range(40):
        prev = im if step else None
        im = grab(); s = screen(im); seen.append(s)
        if os.environ.get('SWEEP_STEPS'):
            im.save(os.path.join(OUT, f'{tag}-step{step:02d}-{s}.png'))
        if s == 'view':
            break
        if s == 'psi':
            # (a discipline with no power left to pick shows no icon: its button, 117,140, shows the next)
            if prev is not None and ImageStat.Stat(ImageChops.difference(im, prev)).mean == [0.0, 0.0, 0.0]:
                click(117, 140, wait=2)
            click(123, 62, wait=2)
        elif s == 'spell':
            click(113, 71, wait=2)
        elif s == 'more':
            click(140, 91, wait=2)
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
    shot(os.path.join(OUT, tag + '-view.png'))
    click(76, 171, wait=2.5); shot(os.path.join(OUT, tag + '-inventory.png'))
    key('Escape', 3); click(165, 92, wait=4); click(122, 171, wait=2); click(PX, PY, wait=2)
    shot(os.path.join(OUT, tag + '-effects.png'))
    key('Escape', 3); click(165, 92, wait=4)
    info = {'spec': spec, 'log': log}
    for tool, args in (('sheetinfo.py', []), ('party.py', []), ('powers.py', []), ('known.py', ['1'])):
        info[tool] = subprocess.run(['python3', os.path.join(PLAYTEST, tool)] + args, capture_output=True, text=True, timeout=60).stdout
    with open(os.path.join(WORK, 'dice.txt'), 'rb') as f:
        f.seek(dice0); info['dice'] = f.read().decode('latin-1')
    json.dump(info, open(os.path.join(OUT, tag + '.json'), 'w'), indent=1)
    if not os.environ.get('SWEEP_KEEP'):
        click(PX, PY, 'right'); click(PX + 48, PY + 16, wait=2); click(PX + 63, PY + 5, wait=2)
        shot(os.path.join(OUT, tag + '-dropped.png'))
    return info


if __name__ == '__main__':
    want = [int(a) for a in sys.argv[1:]]
    for spec in SPECS:
        if not want or spec[0] in want:
            i = make(spec)
            print(spec[1], i['log'][-2:], flush=True)
