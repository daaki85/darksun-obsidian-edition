# ravclick_recomp.py X Y [left|right|none]: ravclick.py's click on Dark Sun Recompiled's Wake of the Ravager
# ($WORK/dsun.pid): the X pointer moved by absolute moves inside the program's window (its size read with
# xdotool, any size) until the game's own pointer (DS:A109h) reads game pixel X,Y (320x200), then a slow press.
# ravclick.py's relative moves can walk the X pointer out of the program's window (the program's pointer
# follows it only over the window): it then stops short and the click lands elsewhere (2026-12-09, the
# creation screen's ADD list). The wide view draws its screens at other places than the game's pixels; the
# loop reads the game's pointer back, so it finds them all the same.
import sys, os, re, struct, argparse, subprocess, time
PT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game
os.environ.setdefault('DISPLAY', ':55')
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
x, y = int(sys.argv[1]), int(sys.argv[2]); how = sys.argv[3] if len(sys.argv) > 3 else 'left'
pid = int(open(os.path.join(WORK, 'dsun.pid')).read().split()[0])
g = connect(argparse.Namespace(pid=pid, host_base=None)); ds = game.find_data_segment(g)
at = lambda: struct.unpack('<HH', g.read(ds * 16 + 0xA109, 4))
win = subprocess.run(['xdotool', 'search', '--pid', str(pid)], capture_output=True, text=True).stdout.split() or \
    subprocess.run(['xdotool', 'search', '--name', 'Recompiled'], capture_output=True, text=True).stdout.split()
geo = subprocess.run(['xdotool', 'getwindowgeometry', win[0]], capture_output=True, text=True).stdout
wx, wy = map(int, re.search(r'Position: (-?\d+),(-?\d+)', geo).groups())
ww, wh = map(int, re.search(r'Geometry: (\d+)x(\d+)', geo).groups())
# (the picture lies under the program's own title bar, 28 rows, inside a 5-pixel grip: runtime/titlebar.h)
wx, wy, ww, wh = wx + 5, wy + 28, ww - 10, wh - 33
kx, ky = ww / 320, wh / 200
subprocess.run(['xdotool', 'windowfocus', win[0]])  # (the program takes clicks only focused)
sx, sy = x * kx, y * ky
for i in range(20):
    subprocess.run(['xdotool', 'mousemove', str(wx + int(sx)), str(wy + int(sy))]); time.sleep(0.3)
    px, py = at()
    if abs(px - x) <= 1 and abs(py - y) <= 1:
        break
    sx = min(ww - 1, max(0, sx + (x - px) * kx * 0.8)); sy = min(wh - 1, max(0, sy + (y - py) * ky * 0.8))
    if i % 3 == 2:  # (a still X pointer: a nudge, so the program sees a move)
        subprocess.run(['xdotool', 'mousemove', str(wx + int(sx) + 2), str(wy + int(sy))]); time.sleep(0.2)
print('pointer', at())
if how != 'none':
    b = '3' if how == 'right' else '1'
    subprocess.run(['xdotool', 'mousedown', b]); time.sleep(0.3); subprocess.run(['xdotool', 'mouseup', b])
