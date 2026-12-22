# cellshimmer.py NAME [CELL]: which parts of a burst of grabs shimmer: every CELL-pixel square (default 40) of
# $WORK/burst/NAME-*.png (ravburst.sh's, or any numbered grabs) whose pixels change across the frames, with how
# many change and their mean colour (blue, violet, green, fire: the run a magic icon cycles); logs/2026-11-29-magic-glows.md.
import glob, os, sys
import numpy as np
from PIL import Image
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
cell = int(sys.argv[2]) if len(sys.argv) > 2 else 40
fs = sorted(glob.glob(os.path.join(WORK, 'burst', sys.argv[1] + '-[0-9]*.png')))
a = np.stack([np.asarray(Image.open(f).convert('RGB')).astype(int) for f in fs])
changed = (a != a[0]).any(axis=3).any(axis=0)
for y0 in range(0, a.shape[1], cell):
    for x0 in range(0, a.shape[2], cell):
        m = changed[y0:y0 + cell, x0:x0 + cell]
        if m.sum() >= 2:
            rgb = tuple(int(v) for v in a[:, y0:y0 + cell, x0:x0 + cell][:, m].reshape(-1, 3).mean(axis=0))
            print(f'x{x0} y{y0}: {int(m.sum())} changing, mean {rgb}')
