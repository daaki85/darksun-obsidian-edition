# viewmatch.py AREA SHOT.png... [--rav] [--game FOLDER]: pictures of the game's window laid over the area editor's picture
# of the same map, to see whether the game draws the ground (its shade above all) as the editor shows it. Finds the place
# by itself, says how many pixels differ, and saves SHOT-diff.png with those in magenta: people, their shadows, the pointer and
# what the mod redraws are always among them. AREA is the region's number (0x32). Daylight only; the window at any size.
#   python3 startat.py --rav 0x32 43 26 --shot /tmp/tyr.png; python3 viewmatch.py --rav 0x32 /tmp/tyr.png
import argparse, os, sys
import numpy as np
from PIL import Image
PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from paths import WORK
from dsloader import regionmap

VIEW = 320, 200
POINTS = 60         # the pixels of a shot that the map is searched for
TOP = 45            # (below the talk box and the button)


def numbers(picture):
    """A colour a pixel as one number, in the VGA's 6 bits a channel."""
    c = np.asarray(picture.convert('RGB')).astype(np.int32) >> 2
    return c[..., 0]*4096 + c[..., 1]*64 + c[..., 2]


def place(whole, shot):
    """Where on the map the shot was taken, and how many of POINTS agree there."""
    rng = np.random.default_rng(1)
    height, width = whole.shape[0]-VIEW[1]+1, whole.shape[1]-VIEW[0]+1
    score = np.zeros((height, width), np.uint8)
    for y, x in zip(rng.integers(TOP, VIEW[1], POINTS), rng.integers(0, VIEW[0], POINTS)):
        score += whole[y:y+height, x:x+width] == shot[y, x]
    y, x = np.unravel_index(score.argmax(), score.shape)
    return int(x), int(y), int(score.max())


def main():
    ap = argparse.ArgumentParser(description="The game's picture of a map against the area editor's.")
    ap.add_argument('area', type=lambda s: int(s, 0))
    ap.add_argument('shots', nargs='+')
    ap.add_argument('--rav', action='store_true', help='Wake of the Ravager')
    ap.add_argument('--game', help='the game folder (default $WORK/inst, or $WORK/rav)')
    a = ap.parse_args()
    folder = a.game or os.path.join(WORK, 'rav' if a.rav else 'inst')
    names = [f'RGN{a.area:03X}.GFF', 'OBJEX.GFF'] if a.rav else [f'RGN{a.area:02X}.GFF', 'SEGOBJEX.GFF']
    files = regionmap.Files([os.path.join(folder, n) for n in (*names, 'GPLDATA.GFF')])
    whole = regionmap.render(files, wake_shadows=True).convert('RGB')
    ground = numbers(whole)
    for name in a.shots:
        shot = numbers(Image.open(name).convert('RGB').resize(VIEW, Image.NEAREST))
        x, y, agree = place(ground, shot)
        differ = ground[y:y+VIEW[1], x:x+VIEW[0]] != shot
        print(f'{name}: at ({x}, {y}), {agree} of {POINTS} points agree; {int(differ.sum())} pixels of {differ.size} differ')
        view = np.array(whole.crop((x, y, x+VIEW[0], y+VIEW[1])))
        view[differ] = 255, 0, 255
        Image.fromarray(view).resize((2*VIEW[0], 2*VIEW[1]), Image.NEAREST).save(os.path.splitext(name)[0] + '-diff.png')


if __name__ == '__main__':
    main()
