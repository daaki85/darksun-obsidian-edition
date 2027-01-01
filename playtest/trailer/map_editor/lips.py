"""where the look card's lips are: the red diamond"""
import subprocess, io
from PIL import Image
import numpy as np
im = np.asarray(Image.open(io.BytesIO(subprocess.run('import -window root -crop 1920x1080+5+28 +repage png:-', shell=True, capture_output=True).stdout)).convert('RGB')).astype(int)
m = (abs(im-np.array([0xa6,0x5f,0x5d])).sum(2) < 60); ys, xs = np.nonzero(m)
best = max(((m[y:y+64:8, x:x+64:8].sum(), x+32, y+32) for y in range(300, 1000, 16) for x in range(0, 1850, 16)))
print(best[1], best[2])
