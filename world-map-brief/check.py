"""Check world map pictures: python3 check.py MOD/obsidian-edition GAME_FOLDER PICTURE.png [...]

GAME_FOLDER holds that game's RESOURCE.GFF. A picture passes at 320x200 or 480x270 with only the game's colors.
Each one that passes is also saved four times as large, beside it.
"""
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, sys.argv[1])
from dsloader import art  # noqa: E402

chunks = art.read_gff((Path(sys.argv[2]) / "RESOURCE.GFF").read_bytes())
colors = {tuple(c) for i, c in enumerate(art.palette_colours(chunks["PAL ", 1000])[:256])
          if not 240 <= i < 248} - {(255, 0, 255), (255, 85, 255)}
failed = False
for name in map(Path, sys.argv[3:]):
    picture = Image.open(name).convert("RGB")
    wrong = [n for n, c in picture.getcolors(1 << 20) if c not in colors]
    good = picture.size in ((320, 200), (480, 270)) and not wrong
    failed |= not good
    print(name.name, picture.size, "passes" if good else f"FAILS: {sum(wrong)} pixels in {len(wrong)} colors the game lacks")
    if good:
        picture.resize((picture.width * 4, picture.height * 4), 0).save(name.with_name(name.stem + "-4x.png"))
sys.exit(failed)
