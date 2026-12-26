# mapfast.py OUT.png [X Y W H]: a picture of the whole region the party is in (or of its map units X Y W H), one map
# unit a pixel, in about a minute: the view is set in memory (CAMERA) and drawn again by
# DSCLOG, not dragged as mapshot.py does, so two runs give
# the same tiles and can be laid side by side (before and after a change of a map). A memory edit: never save after.
# First: no box up, and the combat log panel closed (the key L). The view is put back at the end.
import glob, os, struct, subprocess, sys, time
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(HERE, 'live.py')
exec(open(__file__).read())
from dsloader import freeze, shadows
OUT = sys.argv[1]
X, Y, W, H = map(int, sys.argv[2:6]) if len(sys.argv) > 5 else (0, 0, 2048, 1568)
SCREEN, TOP, BOTTOM = (320, 200), 32, 176  # (above TOP the round button, below BOTTOM the pointer)
SHOTS = os.path.join(GAME, '__support', 'app', 'capture', '*.png')


def camera(place=None):
    if place:
        g.write(ds * 16 + CAMERA, struct.pack('<hh', *place))
        shadows.redraw(gd, header)  # (the number alone changes nothing on the screen)
    return struct.unpack('<hh', g.read(ds * 16 + CAMERA, 4))


def shot():
    """DOSBox's own capture (Ctrl+F5: the 320x200 picture), read once the file is whole."""
    for old in glob.glob(SHOTS):
        os.remove(old)
    subprocess.run(['xdotool', 'key', '--window', window, 'ctrl+F5'], timeout=5)
    for _ in range(60):
        time.sleep(0.05)
        try:
            picture = Image.open(glob.glob(SHOTS)[0]).convert('RGB')
            return picture
        except (IndexError, OSError, SyntaxError):
            pass
    sys.exit('no capture came')


header = freeze.find_header(g.read(0, 0x110000))
window = subprocess.run(['xdotool', 'search', '--class', 'dosbox'], capture_output=True, text=True).stdout.split()[0]
subprocess.run(['python3', os.path.join(HERE, 'click.py'), '160', '190', 'none'], capture_output=True)
home, whole = camera(), Image.new('RGB', (2048, 1568))
rows = sorted({min(max(y, 0), 1568 - SCREEN[1]) for y in range(Y // 16 * 16 - TOP, Y + H, BOTTOM - TOP)})
columns = sorted({min(x, 2048 - SCREEN[0]) for x in range(X // 16 * 16, X + W, SCREEN[0])})
for y in rows:
    for x in columns:
        camera((x, y)); time.sleep(0.4)
        if camera() != (x, y):
            print('the view is at', camera(), 'not at', (x, y))
        top, bottom = 0 if y == 0 else TOP, SCREEN[1] if y == 1568 - SCREEN[1] else BOTTOM
        whole.paste(shot().crop((0, top, SCREEN[0], bottom)), (x, y + top))
camera(home)
whole.crop((X, Y, X + W, Y + H)).save(OUT)
print('done', OUT)
