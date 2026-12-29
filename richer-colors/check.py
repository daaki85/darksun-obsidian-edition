"""Compare the pictures in codex/ with today's: python3 check.py (needs Pillow). Run it in this folder."""
import json
from pathlib import Path
from PIL import Image

here = Path(__file__).resolve().parent
today = json.loads((here / "today" / "manifest.json").read_text())
faults = 0
for name, facts in today.items():
    path = here / "codex" / f"{name}.png"
    if not path.exists():
        print("MISSING", name)
        faults += 1
        continue
    old, new = (Image.open(p).convert("RGBA") for p in (here / "today" / f"{name}.png", path))
    if new.size != old.size:
        print("SIZE", name, new.size, "should be", old.size)
        faults += 1
        continue
    a, b = ([im.getpixel((x, y)) for y in range(im.height) for x in range(im.width)] for im in (old, new))
    wrong = sum(p[3] != q[3] for p, q in zip(a, b))
    drawn = [(p, q) for p, q in zip(a, b) if p[3]]
    shift = [round(sum(q[c] - p[c] for p, q in drawn) / len(drawn)) for c in range(3)]
    if wrong:
        print("OUTLINE", name, wrong, "dots drawn or clear where today's are not")
        faults += 1
    print(f"{name}: {facts['colors']} colors today, {len({q[:3] for _, q in drawn})} new; average red, green, blue moved by {shift}")
print("faults:", faults)
