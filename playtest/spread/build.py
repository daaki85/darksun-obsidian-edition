# build.py: the machine code that keeps two of the party off one square when a fight starts (gamepatch.py's and
# ravager.py's patches party_apart, member_apart and those numbered after them), made from spread.asm with nasm for both
# games, and printed as the Patch lines of each file. Needs the games' DSUN.EXE (DSUN_SL, DSUN_WOTR: the folders).
# `check`: only says whether the files' patches are the ones made here.
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "obsidian-edition"))
from dsloader import gamepatch, ravager  # noqa: E402

# Each part: the patch's name, nasm's defines, its place in the file, and where another patch's six bytes are in it
# (new_okay_*: "New" counts as "Okay"), which stay out of these
GAMES = {"SL": (os.path.join(os.environ.get("DSUN_SL", "/tmp/playtest/inst"), "DSUN.EXE"), gamepatch.PATCHES,
                (("party_apart", ("-DSL",), 0x1DD79, 0x1DE08),)),
         "RAV": (os.path.join(os.environ.get("DSUN_WOTR", "/tmp/playtest/rav"), "DSUN.EXE"), ravager.PATCHES,
                 (("party_apart", ("-DRAV", "-DPART_ALL"), 0x6A6D1, None),
                  ("member_apart", ("-DRAV", "-DPART_ONE"), 0x20B2E, 0x20B62)))}


def made(game):
    """{patch name: (place, original, replacement)} for GAME."""
    path, _, parts = GAMES[game]
    with open(path, "rb") as f:
        exe = f.read()
    out = {}
    for name, defines, at, other in parts:
        with tempfile.TemporaryDirectory() as folder:
            made_file = os.path.join(folder, "out")
            subprocess.run(["nasm", "-w-all", *defines, "-f", "bin", "-o", made_file,
                            os.path.join(HERE, "spread.asm")], check=True)
            with open(made_file, "rb") as f:
                code = f.read()
        pieces = ((at, at + len(code)),) if other is None else ((at, other), (other + 6, at + len(code)))
        if other is not None and code[other - at:other + 6 - at] != exe[other:other + 6]:
            raise SystemExit(f"{game} {name}: {other:X}h isn't as the game has it")
        for number, (start, end) in enumerate(pieces, 1):
            out[name if number == 1 else f"{name}_{number}"] = start, exe[start:end], code[start - at:end - at]
    return out


def lines(name, at, original, replacement):
    def chunks(data, indent):
        rows = [data[i:i + 46].hex() for i in range(0, len(data), 46)]
        return "\n".join(f'{" " * indent}"{row}"' for row in rows)
    return (f'    Patch("{name}", 0x{at:X}, bytes.fromhex(\n{chunks(original, 14)}),\n'
            f"          bytes.fromhex(\n{chunks(replacement, 14)})),")


if __name__ == "__main__":
    wrong = 0
    for game, (_, patches, _) in GAMES.items():
        have = {p.name: (p.offset, p.original, p.replacement) for p in patches}
        for name, patch in made(game).items():
            if sys.argv[1:] != ["check"]:
                print(lines(name, *patch))
            elif have.get(name) != patch:
                wrong = 1
                print(game, name, "isn't what spread.asm makes")
    sys.exit(wrong)
