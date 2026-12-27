# build.py: the machine code of "followers let people pass" (gamepatch.py's and ravager.py's patches follower_pace,
# follower_squares, follower_lift, follower_free and the small ones beside them), made from squares.asm and steps.asm
# with nasm for both games, and printed as the Patch lines of each file. Needs $GAME's DSUN.EXE (DSUN_SL, DSUN_WOTR:
# the folders). `check`: only says whether the files' patches are the ones made here.
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "obsidian-edition"))
from dsloader import gamepatch, ravager  # noqa: E402

# BASE: the file's place of the segment the squares' routines are in
GAMES = {"SL": dict(exe=os.path.join(os.environ.get("DSUN_SL", "/tmp/playtest/inst"), "DSUN.EXE"), base=0x196F0,
                    parts=dict(LIFT=0x26D, FREE=0x20F, MAIN=0x36B), steps=0x209AA, patches=gamepatch.PATCHES),
         "RAV": dict(exe=os.path.join(os.environ.get("DSUN_WOTR", "/tmp/playtest/rav"), "DSUN.EXE"), base=0x1ACF0,
                     parts=dict(LIFT=0x648, FREE=0x1DD, MAIN=0x23B), steps=0x24272, patches=ravager.PATCHES)}
NAMES = dict(LIFT="follower_lift", FREE="follower_free", MAIN="follower_squares")
LABELS = ("who", "peace")


def nasm(source, *arguments):
    """The bytes SOURCE makes and its labels' places in it."""
    with tempfile.TemporaryDirectory() as folder:
        out, listing = os.path.join(folder, "out"), os.path.join(folder, "list")
        subprocess.run(["nasm", "-w-user", *arguments, "-f", "bin", "-o", out, "-l", listing,
                        os.path.join(HERE, source)], check=True)
        labels = {}
        with open(listing) as f:
            for line in f:
                found = re.match(r"\s*\d+ ([0-9A-F]{8}) .*?\s(\w+):", line)
                if found:
                    labels.setdefault(found[2], int(found[1], 16))
        with open(out, "rb") as f:
            return f.read(), labels


def made(game):
    """{patch name: (place, original, replacement)} for GAME."""
    what = GAMES[game]
    with open(what["exe"], "rb") as f:
        exe = f.read()
    places, parts = dict.fromkeys((*LABELS, "remark", "taken"), 0x300), {}
    for _ in range(2):  # (the labels of the first round are the second's)
        for part, at in what["parts"].items():
            code, labels = nasm("squares.asm", f"-D{game}", f"-DPART_{part}",
                                *(f"-D{name.upper()}={places[name]}" for name in LABELS))
            places.update({name: at + place for name, place in labels.items() if name in places})
            parts[part] = code
    moved = gamepatch.relocated(exe)
    out = {}
    for part, code in parts.items():
        at = what["base"] + what["parts"][part]
        code = bytearray(code)
        for place in moved:  # (the words DOS relocates stay)
            if at <= place < at + len(code):
                code[place - at:place - at + 2] = exe[place:place + 2]
        out[NAMES[part]] = at, exe[at:at + len(code)], bytes(code)
    at = what["steps"]
    code, labels = nasm("steps.asm", f"-D{game}", f"-DEXE='{what['exe']}'")
    out["follower_pace"] = at, exe[at:at + len(code)], code
    return out, {**places, **{name: at + labels[name] for name in ("order10", "order18")}}


def lines(name, at, original, replacement):
    def chunks(data, indent):
        rows = [data[i:i + 46].hex() for i in range(0, len(data), 46)]
        return "\n".join(f'{" " * indent}"{row}"' for row in rows)
    return (f'    Patch("{name}", 0x{at:X}, bytes.fromhex(\n{chunks(original, 14)}),\n'
            f"          bytes.fromhex(\n{chunks(replacement, 14)})),")


if __name__ == "__main__":
    wrong = 0
    for game, what in GAMES.items():
        code, places = made(game)
        have = {p.name: (p.offset, p.original, p.replacement) for p in what["patches"]}
        if sys.argv[1:] == ["check"]:
            for name, patch in code.items():
                if have.get(name) != patch:
                    wrong = 1
                    print(game, name, "isn't what these sources make")
            continue
        print(f"# {game}", {name: hex(place) for name, place in places.items()})
        for name, patch in code.items():
            print(lines(name, *patch))
    sys.exit(wrong)
