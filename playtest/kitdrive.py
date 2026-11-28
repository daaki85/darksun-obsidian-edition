# kitdrive.py: helpers for driving Shattered Lands' creation screen by script (kitsweep.py): clicks by the
# game's pointer, the creation sheet's race, classes and kit byte, shots. Imported, not run.
import os, sys, time, struct, subprocess
PLAYTEST = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PLAYTEST)
_f = __file__
__file__ = os.path.join(PLAYTEST, 'live.py')
exec(open(__file__).read())
__file__ = _f
from dsloader import game as G


def pointer():
    return struct.unpack('<HH', g.read(ds * 16 + POINTER, 4))


def click(x, y, how='left', wait=1.2):
    for _ in range(14):
        px, py = pointer()
        if abs(px - x) <= 1 and abs(py - y) <= 1:
            break
        subprocess.run(['xdotool', 'mousemove_relative', '--', str(x - px), str(y - py)])
        time.sleep(0.15)
    b = '3' if how == 'right' else '1'
    subprocess.run(['xdotool', 'mousedown', b]); time.sleep(0.12); subprocess.run(['xdotool', 'mouseup', b])
    time.sleep(wait)


def key(k, wait=1.5):
    w = subprocess.run(['xdotool', 'search', '--class', 'dosbox'], capture_output=True, text=True).stdout.split()[0]
    subprocess.run(['xdotool', 'key', '--window', w, k]); time.sleep(wait)


def sheet():
    return g.read(G.far_pointer(g, ds, 0x119C), 0x48)


def creation():
    s = sheet()
    return {'race': s[0x18], 'classes': list(s[0x21:0x24]), 'kit': s[0x43], 'sphere2': s[0x45] & 7}


def shot(path):
    subprocess.run(['sh', os.path.join(PLAYTEST, 'shot.sh'), path])
