"""python3 check.py FOLDER : compares FOLDER/half-giant and FOLDER/fighter (walk-00.png to walk-14.png) with today's frames.
Needs Pillow and numpy. All measures are on the 1920x1080 screen: your dots are 2 screen dots wide, today's are 3."""
import json, os, sys
import numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__))
for name, info in json.load(open(os.path.join(here, 'frames.json'))).items():
    print(name)
    for i in range(15):
        path = os.path.join(sys.argv[1], name, f'walk-{i:02d}.png')
        if not os.path.exists(path):
            print(f'  walk-{i:02d} MISSING'); continue
        im = Image.open(path).convert('RGBA')
        if list(im.size) != info['canvas']:
            print(f'  walk-{i:02d} WRONG SIZE {im.size}, should be {info["canvas"]}'); continue
        new = np.asarray(im).repeat(2, 0).repeat(2, 1).astype(float)
        old = np.asarray(Image.open(os.path.join(here, name, 'today-on-screen', f'walk-{i:02d}.png'))).astype(float)
        a, b = new[..., 3] > 127, old[..., 3] > 127
        if not a.any():
            print(f'  walk-{i:02d} EMPTY'); continue
        def box(m):
            y, x = np.where(m); return np.array([x.min(), y.min(), x.max(), y.max()])
        soft = ((new[..., 3] > 0) & (new[..., 3] < 255)).sum() // 4
        print(f'  walk-{i:02d} outline overlap {100 * (a & b).sum() / (a | b).sum():3.0f} in 100,'
              f' edges off by (left, top, right, bottom) {(box(a) - box(b)).tolist()},'
              f' average color {new[a][:, :3].mean(0).round().astype(int).tolist()} today {old[b][:, :3].mean(0).round().astype(int).tolist()},'
              f' half-clear dots {soft}')
