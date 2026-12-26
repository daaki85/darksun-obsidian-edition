# groundfilm.py OUT [X Y] [SHOTS] [STEP]: film the map view, to see whether still ground moves. The view is at map units
# X Y, else where it is. SHOTS pictures (40), STEP seconds apart (0.2), go into the folder OUT by DOSBox's own capture.
# Prints how many pixels change and by how much their mean goes up and down. The game cycles colors 224 to 239 (Shattered
# Lands). A real ripple travels, so its mean stays about level (a swing of 2 to 11 seen). A still patch with one of those
# colors goes up and down as one (30 to 70). OUT/changed.png marks the pixels.
# First: no box up, the combat log panel closed (the key L), and the hour set (gameclock.py): the light of the hour
# changes which colors the ground has. The view is set in memory and put back at the end: never save after.
#
#   sh loadsave.sh pens-after-arena; python3 startat.py 0x14 106 70; python3 gameclock.py 8; python3 groundfilm.py /tmp/playtest/ground
import glob, os, struct, subprocess, sys, time
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(HERE, 'live.py')
exec(open(__file__).read())
from dsloader import freeze, shadows
OUT, *numbers = sys.argv[1:]
PLACE = [int(n) for n in numbers[:2]]
SHOTS = int(numbers[2]) if len(numbers) > 2 else 40
STEP = float(numbers[3]) if len(numbers) > 3 else 0.2
TOP, BOTTOM = 32, 176  # (above TOP the round button, below BOTTOM the pointer)
CAPTURES = os.path.join(GAME, '__support', 'app', 'capture', '*.png')
header = freeze.find_header(g.read(0, 0x110000))
window = subprocess.run(['xdotool', 'search', '--class', 'dosbox'], capture_output=True, text=True).stdout.split()[0]


def camera(place):
    g.write(ds * 16 + CAMERA, struct.pack('<hh', *place))
    shadows.redraw(gd, header)  # (the number alone changes nothing on the screen)


def shot():
    """DOSBox's own capture (Ctrl+F5: the 320x200 picture), read once the file is whole."""
    for old in glob.glob(CAPTURES):
        os.remove(old)
    subprocess.run(['xdotool', 'key', '--window', window, 'ctrl+F5'], timeout=5)
    for _ in range(60):
        time.sleep(0.05)
        try:
            return Image.open(glob.glob(CAPTURES)[0]).convert('RGB')
        except (IndexError, OSError, SyntaxError):
            pass
    sys.exit('no capture came')


subprocess.run(['python3', os.path.join(HERE, 'click.py'), '160', '190', 'none'], capture_output=True)
before = struct.unpack('<hh', g.read(ds * 16 + CAMERA, 4))
os.makedirs(OUT, exist_ok=True)
film = []
try:
    if PLACE:
        camera(PLACE)
    time.sleep(0.5)
    start = time.time()
    for n in range(SHOTS):
        time.sleep(max(0, start + n * STEP - time.time()))
        film.append(shot())
finally:
    camera(before)
for n, picture in enumerate(film):
    picture.save(os.path.join(OUT, f'{n:03}.png'))
look = np.stack([np.asarray(picture)[TOP:BOTTOM] for picture in film]).astype(np.int16)
moves = np.ptp(look, axis=0).max(-1) > 8
Image.fromarray((moves * 255).astype(np.uint8)).save(os.path.join(OUT, 'changed.png'))
mean = look[:, moves].mean((1, 2)) if moves.any() else np.zeros(1)
print(f'{moves.sum()} of {moves.size} pixels change; their mean swings by {np.ptp(mean):.1f}')
