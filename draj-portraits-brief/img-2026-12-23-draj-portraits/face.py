"""Turn 32 x 32 portrait PNGs into talk.chunk files, check them, and draw a review sheet.

Run in the repository's obsidian-edition folder:
    python3 face.py sheet.png PALETTE_JSON NAME [NAME ...]
Each art/grey-isles/sl/NAME/talk.png becomes art/grey-isles/sl/NAME/talk.chunk.
PALETTE_JSON is safe-colors.json from this folder: only these numbers may be used.
"""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, ".")
from dsloader import art, icons  # noqa: E402

out, colours = sys.argv[1], {int(k): tuple(v) for k, v in json.loads(Path(sys.argv[2]).read_text()).items()}
number = {}
for n, rgb in colours.items():
    number.setdefault(rgb, n)  # (two numbers of one color: the lower one)
names, bad = sys.argv[3:], False
sheet = Image.new("RGB", (len(names) * 180 + 10, 180), (30, 28, 42))
for i, name in enumerate(names):
    folder = Path("art/grey-isles/sl") / name
    picture = Image.open(folder / "talk.png").convert("RGBA")
    pixels = list(picture.getdata())
    wrong = {p for p in pixels if p[3] != 255 or p[:3] not in number}
    if picture.size != (32, 32) or wrong:
        print(name, "WRONG:", picture.size, "pixels not in the palette:", sorted(wrong)[:8])
        bad = True
        continue
    rows = [[number[p[:3]] for p in pixels[y * 32:y * 32 + 32]] for y in range(32)]
    chunk = icons.encode(rows)
    width, height, back = art.decode_frame(chunk)
    assert (width, height) == (32, 32) and [list(r) for r in back] == rows, name
    (folder / "talk.chunk").write_bytes(chunk)
    print(name, "ok,", len({p for r in rows for p in r}), "colors")
    face = picture.convert("RGB")
    sheet.paste(face, (i * 180 + 10, 8))
    sheet.paste(face.resize((128, 128), Image.NEAREST), (i * 180 + 10, 46))
sheet.save(out)
sys.exit(bad)
