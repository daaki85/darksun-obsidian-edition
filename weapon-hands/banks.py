#!/usr/bin/env python3
"""The House Guard's pictures: out of the mod as PNGs, and back into it.

    python3 banks.py out REPO FOLDER     write the 38 pictures and frames.json into FOLDER
    python3 banks.py in  REPO FOLDER     write both games' banks and foot points from FOLDER

REPO is the checkout's inner obsidian-edition folder. A PNG is indexed: a pixel's number is the game's own color
number, 0 is clear. Draw for Shattered Lands. "in" makes Wake's copy itself, with wake-colors.json.
"""
import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
PARTS = {"base": 15, "combat": 11, "change": 12}


def main(way, repo, folder):
    repo, folder = Path(repo).resolve(), Path(folder)
    sys.path.insert(0, str(repo))
    from dsloader import art, sprites
    root = repo / "art" / "grey-isles"
    colors = json.loads((HERE / "colors.json").read_text())
    if way == "out":
        feet = json.loads((root / "sl" / "anchors.json").read_text())["guard"]
        table = [255, 0, 255] * 256
        for number, rgb in colors.items():
            table[3 * int(number):3 * int(number) + 3] = rgb
        folder.mkdir(parents=True, exist_ok=True)
        frames = {}
        for part, count in PARTS.items():
            chunk = (root / "sl" / "guard" / f"{part}.chunk").read_bytes()
            for i in range(count):
                w, h, rows = art.decode_frame(chunk, i)
                im = Image.new("P", (w, h))
                im.putpalette(table)
                im.putdata([p or 0 for row in rows for p in row])
                im.save(folder / f"{part}-{i:02}.png", transparency=0)
                frames[f"{part}-{i:02}"] = {"size": [w, h], "foot": feet[part][i]}
        text = ",\n".join(f' "{k}": {json.dumps(v)}' for k, v in frames.items())
        (folder / "frames.json").write_text("{\n" + text + "\n}\n")
        return
    wake = {int(k): v for k, v in json.loads((HERE / "wake-colors.json").read_text()).items()}
    frames = json.loads((folder / "frames.json").read_text())
    feet = {}
    for part, count in PARTS.items():
        pictures = []
        feet[part] = []
        for i in range(count):
            name = f"{part}-{i:02}"
            im = Image.open(folder / f"{name}.png")
            assert im.mode == "P", f"{name}: keep the PNG indexed"
            w, h = im.size
            assert max(w, h) <= 64, f"{name}: 64 by 64 at most"
            data = list(im.tobytes())
            unknown = {p for p in data if p and p not in wake}
            assert not unknown, f"{name}: color numbers outside colors.json: {sorted(unknown)}"
            pictures.append([[p or None for p in data[y * w:y * w + w]] for y in range(h)])
            feet[part].append(frames[name]["foot"])
        (root / "sl" / "guard" / f"{part}.chunk").write_bytes(sprites.encode_frames(pictures))
        (root / "wr" / "guard" / f"{part}.chunk").write_bytes(
            sprites.encode_frames([[[p and wake[p] for p in row] for row in rows] for rows in pictures]))
    for path in (root / "sl" / "anchors.json", root / "anchors.json"):
        table = json.loads(path.read_text())
        table["guard"] = feet
        path.write_text(json.dumps(table, indent=1) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:4])
